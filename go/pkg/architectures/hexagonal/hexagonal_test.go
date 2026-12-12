package hexagonal_test

import (
	"context"
	"testing"

	"github.com/stretchr/testify/assert"
	"github.com/stretchr/testify/require"

	"github.com/sylhare/DesignPattern/go/pkg/architectures/hexagonal/adapters"
	"github.com/sylhare/DesignPattern/go/pkg/architectures/hexagonal/application"
	"github.com/sylhare/DesignPattern/go/pkg/architectures/hexagonal/domain"
)

func TestHexagonalArchitecture_Transfer(t *testing.T) {
	ctx := context.Background()

	t.Run("successfully transfers funds between two accounts", func(t *testing.T) {
		repo := adapters.NewInMemoryAccountRepository()
		service := application.NewTransferService(repo)

		acc1, err := domain.NewAccount("acc-1", "Alice", 100.0)
		require.NoError(t, err)
		acc2, err := domain.NewAccount("acc-2", "Bob", 50.0)
		require.NoError(t, err)

		require.NoError(t, repo.Save(ctx, acc1))
		require.NoError(t, repo.Save(ctx, acc2))

		err = service.Transfer(ctx, "acc-1", "acc-2", 40.0)
		require.NoError(t, err)

		updatedAcc1, err := repo.FindByID(ctx, "acc-1")
		require.NoError(t, err)
		assert.Equal(t, 60.0, updatedAcc1.Balance)

		updatedAcc2, err := repo.FindByID(ctx, "acc-2")
		require.NoError(t, err)
		assert.Equal(t, 90.0, updatedAcc2.Balance)
	})

	t.Run("fails when source account has insufficient balance", func(t *testing.T) {
		repo := adapters.NewInMemoryAccountRepository()
		service := application.NewTransferService(repo)

		acc1, err := domain.NewAccount("acc-1", "Alice", 20.0)
		require.NoError(t, err)
		acc2, err := domain.NewAccount("acc-2", "Bob", 50.0)
		require.NoError(t, err)

		require.NoError(t, repo.Save(ctx, acc1))
		require.NoError(t, repo.Save(ctx, acc2))

		err = service.Transfer(ctx, "acc-1", "acc-2", 50.0)
		require.ErrorIs(t, err, domain.ErrInsufficientFunds)

		// State must remain unchanged
		updatedAcc1, _ := repo.FindByID(ctx, "acc-1")
		assert.Equal(t, 20.0, updatedAcc1.Balance)
		updatedAcc2, _ := repo.FindByID(ctx, "acc-2")
		assert.Equal(t, 50.0, updatedAcc2.Balance)
	})

	t.Run("fails when transfer amount is non-positive", func(t *testing.T) {
		repo := adapters.NewInMemoryAccountRepository()
		service := application.NewTransferService(repo)

		err := service.Transfer(ctx, "acc-1", "acc-2", 0.0)
		require.ErrorIs(t, err, domain.ErrInvalidAmount)

		err = service.Transfer(ctx, "acc-1", "acc-2", -10.0)
		require.ErrorIs(t, err, domain.ErrInvalidAmount)
	})

	t.Run("fails when account is not found", func(t *testing.T) {
		repo := adapters.NewInMemoryAccountRepository()
		service := application.NewTransferService(repo)

		acc1, _ := domain.NewAccount("acc-1", "Alice", 100.0)
		require.NoError(t, repo.Save(ctx, acc1))

		err := service.Transfer(ctx, "acc-1", "acc-nonexistent", 25.0)
		require.ErrorIs(t, err, domain.ErrAccountNotFound)
	})

	t.Run("fails when transferring to same account", func(t *testing.T) {
		repo := adapters.NewInMemoryAccountRepository()
		service := application.NewTransferService(repo)

		err := service.Transfer(ctx, "acc-1", "acc-1", 10.0)
		require.ErrorIs(t, err, application.ErrSameAccount)
	})

	t.Run("validates account domain invariants", func(t *testing.T) {
		_, err := domain.NewAccount("", "Alice", 50.0)
		require.ErrorIs(t, err, domain.ErrInvalidAccount)

		_, err = domain.NewAccount("acc-1", "", 50.0)
		require.ErrorIs(t, err, domain.ErrInvalidAccount)

		_, err = domain.NewAccount("acc-1", "Alice", -10.0)
		require.Error(t, err)
	})
}
